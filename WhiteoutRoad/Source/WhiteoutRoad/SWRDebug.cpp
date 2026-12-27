#include "SWRDebug.h"
#include "WRDirector.h"
#include "WRGame.h"
#include "WRAudio.h"
#include "WRTuning.h"
#include "Brushes/SlateColorBrush.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SNullWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

int32 SWRDebug::Tab = 0;
bool SWRDebug::bRight = false;

namespace
{
	const FLinearColor DbText(0.86f, 0.88f, 0.92f);
	const FLinearColor DbDim(0.55f, 0.59f, 0.66f);
	const FLinearColor DbAmber(1.0f, 0.66f, 0.22f);

	FSlateFontInfo DbFont(int32 Size, const TCHAR* Face) { return FCoreStyle::GetDefaultFontStyle(Face, Size); }

	TSharedRef<STextBlock> DbLabel(const FString& S, int32 Size, const FLinearColor& Color = DbText, const TCHAR* Face = TEXT("Regular"), bool bWrap = true)
	{
		return SNew(STextBlock).Text(FText::FromString(S)).Font(DbFont(Size, Face)).ColorAndOpacity(Color).AutoWrapText(bWrap);
	}

	FButtonStyle DbStyle(const FLinearColor& Normal, const FLinearColor& Hover, const FLinearColor& Pressed)
	{
		FButtonStyle S;
		S.SetNormal(FSlateColorBrush(Normal));
		S.SetHovered(FSlateColorBrush(Hover));
		S.SetPressed(FSlateColorBrush(Pressed));
		S.SetDisabled(FSlateColorBrush(FLinearColor(0.03f, 0.03f, 0.035f, 0.85f)));
		S.SetNormalPadding(FMargin(9, 5));
		S.SetPressedPadding(FMargin(9, 6, 9, 4));
		return S;
	}
	const FButtonStyle& DbPlain() { static const FButtonStyle S = DbStyle(FLinearColor(0.09f, 0.11f, 0.15f, 1.f), FLinearColor(0.18f, 0.24f, 0.34f, 1.f), FLinearColor(0.30f, 0.38f, 0.52f, 1.f)); return S; }
	const FButtonStyle& DbOn() { static const FButtonStyle S = DbStyle(FLinearColor(0.45f, 0.26f, 0.05f, 1.f), FLinearColor(0.58f, 0.34f, 0.08f, 1.f), FLinearColor(0.68f, 0.42f, 0.12f, 1.f)); return S; }

	/** A number with as many places as its steps have. */
	FString DbNumber(double V, double Step)
	{
		const int32 Places = Step >= 1.0 ? 0 : (Step >= 0.1 ? 1 : 2);
		return Places == 0 ? FString::FromInt(FMath::RoundToInt32(V)) : (Places == 1 ? FString::Printf(TEXT("%.1f"), V) : FString::Printf(TEXT("%.2f"), V));
	}

	/** The first words of a text of the data files, to tell one outcome from another. */
	FString DbExcerpt(const FWRJ& Text)
	{
		FString S = Text.IsArr() ? (Text[0].IsObj() ? Text[0][TEXT("text")] : Text[0]).S() : (Text.IsObj() ? Text[TEXT("text")].S() : Text.S());
		int32 Space = INDEX_NONE;
		if (S.StartsWith(TEXT("@")) && S.FindChar(TEXT(' '), Space)) { S = S.Mid(Space + 1); }
		return S.Len() > 74 ? S.Left(72) + TEXT("...") : S;
	}
}

// ------------------------------------------------------------------ the window

UWRGame* SWRDebug::Game() const
{
	const AWRDirector* D = Director.Get();
	return D ? D->GetGame() : nullptr;
}

void SWRDebug::Construct(const FArguments& InArgs)
{
	Director = InArgs._Director;
	SetVisibility(EVisibility::SelfHitTestInvisible); // beside the window the game is clicked as always
	BuildFrame();
}

FString SWRDebug::Signature() const
{
	const AWRDirector* D = Director.Get();
	UWRGame* G = Game();
	if (!D || !G) { return FString(); }
	FString S = FString::Printf(TEXT("%d|%s|%s|%s|%d|%d|"), Tab, *G->GetOpeningId(), *G->GetCarId(), *D->GetPlace(), D->IsMenu() ? 1 : 0, G->GetDay() > 0 ? 1 : 0);
	S += D->GetShotKey() + TEXT("|") + (D->HasPlaceLight() ? TEXT("1|") : TEXT("0|")) + FString::Join(G->GetPartyIds(), TEXT(",")) + TEXT("|") + (G->GetSeenEvents().Num() ? G->GetSeenEvents().Last() : FString());
	return S;
}

void SWRDebug::Tick(const FGeometry& AllottedGeometry, const double InCurrentTime, const float InDeltaTime)
{
	SCompoundWidget::Tick(AllottedGeometry, InCurrentTime, InDeltaTime);
	// never from inside a button that is part of the page
	if (bRebuild || Signature() != BuiltFor) {
		BuildPage();
		// built while it is being drawn: without this the new widgets have no size for one frame
		SlatePrepass(GetPrepassLayoutScaleMultiplier());
	}
}

void SWRDebug::BuildFrame()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const auto Button = [](TAttribute<FText> Label, TFunction<void()> Do, TFunction<bool()> Lit = nullptr) -> TSharedRef<SWidget>
	{
		TSharedRef<STextBlock> Words = SNew(STextBlock).Text(Label).Font(DbFont(11, TEXT("Bold"))).ColorAndOpacity_Lambda([Lit]() { return FSlateColor(Lit && Lit() ? DbAmber : DbText); });
		return SNew(SButton).IsFocusable(false).ButtonStyle(&DbPlain()).OnClicked_Lambda([Do]() { Do(); return FReply::Handled(); })[Words];
	};
	const auto Words = [](const TCHAR* S) { return TAttribute<FText>(FText::FromString(S)); };

	TSharedRef<SVerticalBox> Col = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)[DbLabel(TEXT("DEBUG MENU"), 15, FLinearColor::White, TEXT("Bold"), false)]
			+ SHorizontalBox::Slot().AutoWidth().Padding(4, 0, 0, 0)[Button(Words(TEXT("Other side")), [this]() { bRight = !bRight; BuildFrame(); })]
			+ SHorizontalBox::Slot().AutoWidth().Padding(4, 0, 0, 0)[Button(Words(TEXT("Close (F8)")), [Dir]() { if (AWRDirector* D = Dir.Get()) { D->ToggleDebug(); } })]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)
		[
			SNew(STextBlock).Font(DbFont(11, TEXT("Regular"))).AutoWrapText(true)
			.Text_Lambda([Dir]()
			{
				const AWRDirector* D = Dir.Get();
				if (!D) { return FText::GetEmpty(); }
				return FText::FromString(D->GetTuning().ChangesRules() ? TEXT("You have changed rules or odds, so no run is saved or unlocks anything. Undo those sliders and start a new run to play for real.")
					: (D->IsTestRun() ? TEXT("This is a test run: it is not saved and unlocks nothing.") : TEXT("Light, camera, sound and pace can be set at any time. Jumping, or changing rules or the run, makes it a test run that is not saved.")));
			})
			.ColorAndOpacity_Lambda([Dir]() { const AWRDirector* D = Dir.Get(); return FSlateColor(D && D->IsTestRun() ? DbAmber : DbDim); })
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 6)[SAssignNew(TabBox, SBox)]
		+ SVerticalBox::Slot().FillHeight(1.f)[SAssignNew(Page, SScrollBox)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()
			[Button(TAttribute<FText>::CreateLambda([Dir]() { const AWRDirector* D = Dir.Get(); return FText::FromString(D && D->IsFrozen() ? TEXT("Let it go on") : TEXT("Freeze the scene")); }),
				[Dir]() { if (AWRDirector* D = Dir.Get()) { D->SetFrozen(!D->IsFrozen()); } }, [Dir]() { const AWRDirector* D = Dir.Get(); return D && D->IsFrozen(); })]
			+ SHorizontalBox::Slot().AutoWidth().Padding(6, 0, 0, 0)
			[Button(TAttribute<FText>::CreateLambda([this, Dir]() { const AWRDirector* D = Dir.Get(); return FText::FromString(bCopied ? FString(TEXT("Copied")) : FString::Printf(TEXT("Copy my changes (%d)"), D ? D->GetTuning().Num() : 0)); }),
				[this, Dir]() { if (AWRDirector* D = Dir.Get()) { D->CopyTuning(); bCopied = true; } }, [this]() { return bCopied; })]
			+ SHorizontalBox::Slot().AutoWidth().Padding(6, 0, 0, 0)
			[Button(TAttribute<FText>::CreateLambda([this]() { return FText::FromString(bAskReset ? TEXT("Really, all sliders?") : TEXT("Undo all sliders")); }),
				[this, Dir]() { AWRDirector* D = Dir.Get(); if (bAskReset && D) { D->ResetTuned(FString()); } bAskReset = !bAskReset; bCopied = false; }, [this]() { return bAskReset; })]
		];

	// a click or a turn of the wheel on the window is the window's: under it lies the game, where a click goes on to the next line
	ChildSlot
	[
		SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
		+ SOverlay::Slot().HAlign(bRight ? HAlign_Right : HAlign_Left).VAlign(VAlign_Fill).Padding(14)
		[
			SNew(SBox).WidthOverride(520)
			[
				SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.006f, 0.008f, 0.014f, 0.93f)).Padding(FMargin(16, 12))
				.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
				.OnMouseDoubleClick_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
				[Col]
			]
		]
	];
	BuildPage();
}

void SWRDebug::BuildTabs()
{
	const AWRDirector* D = Director.Get();
	if (!D || !TabBox.IsValid()) { return; }
	const TArray<FWRKnobTab>& Tabs = D->GetTuning().GetTabs();
	TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const int32 PerRow = 5;
	for (int32 From = 0; From < Tabs.Num(); From += PerRow)
	{
		TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
		for (int32 i = From; i < From + PerRow; ++i)
		{
			if (!Tabs.IsValidIndex(i)) { Row->AddSlot().FillWidth(1.f)[SNullWidget::NullWidget]; continue; }
			Row->AddSlot().FillWidth(1.f).Padding(0, 0, 4, 4)
			[
				SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ButtonStyle(i == Tab ? &DbOn() : &DbPlain())
				.OnClicked_Lambda([this, i]() { Tab = i; bRebuild = true; if (Page.IsValid()) { Page->SetScrollOffset(0.f); } return FReply::Handled(); })
				[DbLabel(Tabs[i].Name, 11, FLinearColor::White, TEXT("Bold"), false)]
			];
		}
		Rows->AddSlot().AutoHeight()[Row];
	}
	TabBox->SetContent(Rows);
}

void SWRDebug::BuildPage()
{
	bRebuild = false;
	bAskReset = bCopied = false;
	BuiltFor = Signature();
	BuildTabs();
	const float Scrolled = Page->GetScrollOffset();
	Page->ClearChildren();
	Page->SetScrollOffset(Scrolled);
	const AWRDirector* D = Director.Get();
	if (!D || !Game()) { return; }
	const TArray<FWRKnobTab>& Tabs = D->GetTuning().GetTabs();
	if (!Tabs.IsValidIndex(Tab)) { Tab = 0; }
	if (!Tabs.IsValidIndex(Tab)) { Note(TEXT("data/debug.json could not be read, so there is nothing to show.")); return; }
	const FWRKnobTab& T = Tabs[Tab];
	if (T.Panel == TEXT("goto")) { PageGoTo(); }
	else if (T.Panel == TEXT("run")) { PageRun(); }
	else if (T.Panel == TEXT("people")) { PagePeople(); }
	else if (T.Panel == TEXT("event")) { PageEvent(); }
	else if (T.Panel == TEXT("place")) { PagePlace(); }
	else if (T.Panel == TEXT("shot")) { PageShot(); }
	else if (T.Panel == TEXT("sound")) { PageSound(); }
	for (const FWRKnobGroup& G : T.Groups)
	{
		Heading(G.Name, G.Note);
		for (const FWRKnob& K : G.Knobs) { Knob(K); }
	}
}

// ------------------------------------------------------------------ the parts of a page

void SWRDebug::Heading(const FString& Name, const FString& Words)
{
	Page->AddSlot().Padding(0, 10, 0, 4)[DbLabel(Name.ToUpper(), 11, DbAmber, TEXT("Bold"))];
	if (!Words.IsEmpty()) { Note(Words); }
}

void SWRDebug::Note(const FString& Words)
{
	Page->AddSlot().Padding(0, 0, 8, 5)[DbLabel(Words, 11, DbDim)];
}

void SWRDebug::Slider(const FString& Label, const FString& Hint, double Min, double Max, double Step, TFunction<double()> Get, TFunction<void(double)> Set, TFunction<bool()> IsChanged, TFunction<void()> Reset)
{
	const double Span = FMath::Max(1.e-6, Max - Min);
	const auto Put = [this, Min, Max, Step, Get, Set](double V) { const double To = FWRTuning::Snap(V, Min, Max, Step); if (FMath::Abs(To - Get()) > 1.e-6) { bCopied = false; Set(To); } };
	const auto Nudge = [Put, Get](const TCHAR* Sign, double By) -> TSharedRef<SWidget>
	{
		return SNew(SButton).IsFocusable(false).ButtonStyle(&DbPlain()).OnClicked_Lambda([Put, Get, By]() { Put(Get() + By); return FReply::Handled(); })[DbLabel(Sign, 11, DbText, TEXT("Bold"), false)];
	};
	Page->AddSlot().Padding(0, 0, 8, 3)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
		[
			SNew(STextBlock).Text(FText::FromString(Label)).ToolTipText(FText::FromString(Hint)).Font(DbFont(11, TEXT("Regular"))).AutoWrapText(true)
			.ColorAndOpacity_Lambda([IsChanged]() { return FSlateColor(IsChanged && IsChanged() ? DbAmber : DbText); })
		]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(130).HeightOverride(20)
			[
				SNew(SSlider).IsFocusable(false).SliderBarColor(FLinearColor(0.28f, 0.33f, 0.42f)).SliderHandleColor(FLinearColor(0.9f, 0.92f, 0.96f))
				.Value_Lambda([Get, Min, Span]() { return (float)FMath::Clamp((Get() - Min) / Span, 0.0, 1.0); })
				.OnValueChanged_Lambda([Put, Min, Span](float A) { Put(Min + A * Span); })
			]
		]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(46).HAlign(HAlign_Center)
			[SNew(STextBlock).Font(DbFont(11, TEXT("Bold"))).ColorAndOpacity(FLinearColor::White).Text_Lambda([Get, Step]() { return FText::FromString(DbNumber(Get(), Step)); })]
		]
		+ SHorizontalBox::Slot().AutoWidth()[Nudge(TEXT("-"), -Step)]
		+ SHorizontalBox::Slot().AutoWidth().Padding(3, 0, 0, 0)[Nudge(TEXT("+"), Step)]
		+ SHorizontalBox::Slot().AutoWidth().Padding(3, 0, 0, 0)
		[
			SNew(SBox).WidthOverride(46)
			[
				SNew(SButton).IsFocusable(false).ButtonStyle(&DbPlain()).HAlign(HAlign_Center)
				.Visibility_Lambda([IsChanged, Reset]() { return Reset && IsChanged && IsChanged() ? EVisibility::Visible : EVisibility::Hidden; })
				.OnClicked_Lambda([this, Reset]() { bCopied = false; if (Reset) { Reset(); } return FReply::Handled(); })
				[DbLabel(TEXT("undo"), 10, DbAmber, TEXT("Regular"), false)]
			]
		]
	];
}

void SWRDebug::Switch(const FString& Label, const FString& Hint, TFunction<bool()> Get, TFunction<void(bool)> Set, TFunction<bool()> IsChanged, TFunction<void()> Reset)
{
	Page->AddSlot().Padding(0, 0, 8, 3)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
		[
			SNew(STextBlock).Text(FText::FromString(Label)).ToolTipText(FText::FromString(Hint)).Font(DbFont(11, TEXT("Regular"))).AutoWrapText(true)
			.ColorAndOpacity_Lambda([IsChanged]() { return FSlateColor(IsChanged && IsChanged() ? DbAmber : DbText); })
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SBox).WidthOverride(70)
			[
				SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ButtonStyle(&DbPlain())
				.OnClicked_Lambda([this, Get, Set]() { bCopied = false; Set(!Get()); return FReply::Handled(); })
				[
					SNew(STextBlock).Font(DbFont(11, TEXT("Bold"))).Text_Lambda([Get]() { return FText::FromString(Get() ? TEXT("Yes") : TEXT("No")); })
					.ColorAndOpacity_Lambda([Get]() { return FSlateColor(Get() ? DbAmber : DbDim); })
				]
			]
		]
		+ SHorizontalBox::Slot().AutoWidth().Padding(3, 0, 0, 0)
		[
			SNew(SBox).WidthOverride(46)
			[
				SNew(SButton).IsFocusable(false).ButtonStyle(&DbPlain()).HAlign(HAlign_Center)
				.Visibility_Lambda([IsChanged, Reset]() { return Reset && IsChanged && IsChanged() ? EVisibility::Visible : EVisibility::Hidden; })
				.OnClicked_Lambda([this, Reset]() { bCopied = false; if (Reset) { Reset(); } return FReply::Handled(); })
				[DbLabel(TEXT("undo"), 10, DbAmber, TEXT("Regular"), false)]
			]
		]
	];
}

void SWRDebug::Buttons(const TArray<FButton>& List, int32 PerRow)
{
	for (int32 From = 0; From < List.Num(); From += PerRow)
	{
		TSharedRef<SHorizontalBox> Row = SNew(SHorizontalBox);
		for (int32 i = From; i < From + PerRow; ++i)
		{
			if (!List.IsValidIndex(i)) { Row->AddSlot().FillWidth(1.f)[SNullWidget::NullWidget]; continue; }
			const FButton B = List[i];
			Row->AddSlot().FillWidth(1.f).Padding(0, 0, 4, 4)
			[
				SNew(SButton).IsFocusable(false).ButtonStyle(&DbPlain())
				.OnClicked_Lambda([this, B]() { B.Do(); bRebuild = true; return FReply::Handled(); })
				[
					SNew(STextBlock).Text(FText::FromString(B.Label)).Font(DbFont(11, TEXT("Regular"))).AutoWrapText(true)
					.ColorAndOpacity_Lambda([B]() { return FSlateColor(B.Lit && B.Lit() ? DbAmber : DbText); })
				]
			];
		}
		Page->AddSlot().Padding(0, 0, 4, 0)[Row];
	}
}

void SWRDebug::Knob(const FWRKnob& K)
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const FString Path = K.Path;
	const auto Get = [Dir, K]() { const AWRDirector* D = Dir.Get(); return D ? D->GetTuning().Shown(K) : K.Default; };
	const auto Set = [Dir, K](double V) { if (AWRDirector* D = Dir.Get()) { D->SetTuned(K.Path, V, K.Default); } };
	const auto Changed = [Dir, Path]() { const AWRDirector* D = Dir.Get(); return D && D->GetTuning().IsChanged(Path); };
	const auto Reset = [Dir, Path]() { if (AWRDirector* D = Dir.Get()) { D->ResetTuned(Path); } };
	if (K.bSwitch) { Switch(K.Label, K.Hint, [Get]() { return Get() > 0.5; }, [Set](bool bOn) { Set(bOn ? 1.0 : 0.0); }, Changed, Reset); }
	else { Slider(K.Label, K.Hint, K.Min, K.Max, K.Step, Get, Set, Changed, Reset); }
}

void SWRDebug::Value(const FString& Label, const FString& Path, double Min, double Max, double Step, double Default, const FString& Hint)
{
	FWRKnob K;
	K.Label = Label; K.Path = Path; K.Min = Min; K.Max = Max; K.Step = Step; K.Default = Default; K.Hint = Hint;
	Knob(K);
}

// ------------------------------------------------------------------ the pages that depend on the run

void SWRDebug::PageGoTo()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const FWRData* Data = Game()->GetData();
	const auto Go = [Dir](const FString& Where) { return [Dir, Where]() { if (AWRDirector* D = Dir.Get()) { D->DebugGo(Where); } }; };

	Heading(TEXT("Openings"), TEXT("From the start, locked ones too. The second row leaves out the cinematic."));
	TArray<FButton> List, Quick;
	for (const FString& Id : Data->OpeningIds)
	{
		const FString Title = Dir->GetProfile().Title(Id);
		List.Add({ Title, [Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->DebugOpening(Id, true); } }, nullptr });
		Quick.Add({ Title + TEXT(" (no intro)"), [Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->DebugOpening(Id, false); } }, nullptr });
	}
	Buttons(List); Buttons(Quick);

	Heading(TEXT("The day"), TEXT("Goes on with the people, the car and the supplies you have now. In an opening, whoever fits gets in first."));
	const int32 Days = Data->Config[TEXT("days")].I();
	Slider(TEXT("Go to day"), TEXT("Counts for the next button you press on this page."), 1, Days, 1, [this, Days]() { const UWRGame* G = Game(); return G ? (double)(G->DebugWantDay > 0 ? G->DebugWantDay : FMath::Clamp(G->GetDay(), 1, Days)) : 1.0; },
		[this](double V) { if (UWRGame* G = Game()) { G->DebugWantDay = FMath::RoundToInt32(V); } });
	Buttons({ { TEXT("Morning"), Go(TEXT("morning")), nullptr }, { TEXT("Rations"), Go(TEXT("rations")), nullptr }, { TEXT("Choose the road"), Go(TEXT("road")), nullptr },
		{ TEXT("Arrive at a stop"), Go(TEXT("stop")), nullptr }, { TEXT("Second stop"), Go(TEXT("beforedark")), nullptr }, { TEXT("Night camp"), Go(TEXT("night")), nullptr }, { TEXT("Somebody walks off"), Go(TEXT("walkoff")), nullptr }, { TEXT("The last leg"), Go(TEXT("lastleg")), nullptr } });
	Heading(TEXT("On foot"), TEXT("The night watch is played as soon as you press \"Stand your watch\". How hard it is: Rules, The night watch."));
	Buttons({ { TEXT("Night watch, quiet"), Go(TEXT("watch")), nullptr }, { TEXT("Night watch, half asleep"), Go(TEXT("watch:stray")), nullptr }, { TEXT("Night watch, somebody walks off"), Go(TEXT("watch:walk")), nullptr },
		{ TEXT("The same, in the car"), Go(TEXT("watch:car")), nullptr }, { TEXT("The same, in a cabin"), Go(TEXT("watch:cabin")), nullptr } });
	TArray<FButton> Sites;
	const FWRJ& S = Data->Scavenge[TEXT("sites")];
	for (int32 i = 0; i < S.Keys.Num(); ++i) { Sites.Add({ S.Vals[i][TEXT("label")].Truthy() ? S.Vals[i][TEXT("label")].S() : S.Keys[i], Go(TEXT("scavenge:") + S.Keys[i]), nullptr }); }
	Buttons(Sites, 2);

	struct FDeck { const TCHAR* Key; const TCHAR* Value; };
	const FDeck Decks[] = { { TEXT("road"), TEXT("On the road") }, { TEXT("stop"), TEXT("At a stop") }, { TEXT("night"), TEXT("At night") }, { TEXT("special"), TEXT("The big ones") }, { TEXT("built"), TEXT("Built for this run") } };
	for (const FDeck& Deck : Decks)
	{
		TArray<FButton> Events;
		const UWRGame* Run = Game();
		const bool bBuilt = Deck.Key == FString(TEXT("built")); // these differ from run to run, so they go by their ids
		if (bBuilt && (!Run || !Run->GetBuiltEvents().Len())) { continue; }
		for (const FWRJ& E : bBuilt ? Run->GetBuiltEvents().Arr : Data->Events.Arr)
		{
			if (!bBuilt && E[TEXT("deck")].S() != Deck.Key) { continue; }
			const FString Id = E[TEXT("id")].S();
			Events.Add({ (bBuilt ? Id : E[TEXT("title")].S()) + (Id == TEXT("x_narrows_hold") ? TEXT(" (holding it)") : TEXT("")), [Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->DebugEvent(Id); } },
				[this, Id]() { const UWRGame* G = Game(); return G && G->GetSeenEvents().Num() && G->GetSeenEvents().Last() == Id; } });
		}
		Heading(Deck.Value, Deck.Key == FString(TEXT("night")) ? TEXT("How many are awake is set under This run.") : (Deck.Key == FString(TEXT("road")) ? TEXT("What an event needs (weather, a person, something you did before) is arranged for you.") : TEXT("")));
		Buttons(Events);
	}

	Heading(TEXT("Endings"));
	const FWRJ& E = Data->Ending;
	TArray<FButton> Ends = { { TEXT("The question at the gate"), Go(TEXT("gate")), nullptr }, { TEXT("Port Ansel, reached"), Go(TEXT("arrived")), nullptr }, { E[TEXT("stayed")][TEXT("title")].S() + TEXT(" (you stayed)"), Go(TEXT("stayed")), nullptr } };
	for (const FWRJ& B : E[TEXT("bad")].Arr) { Ends.Add({ B[TEXT("title")].S(), Go(TEXT("bad:") + B[TEXT("id")].S()), nullptr }); }
	Ends.Add({ TEXT("Where the road splits"), Go(TEXT("fork")), nullptr });
	for (const FWRJ& W : Data->Places[TEXT("places")].Arr) { for (const FWRJ& X : W[TEXT("ends")].Arr) { Ends.Add({ X[TEXT("title")].S(), Go(TEXT("place:") + W[TEXT("id")].S() + TEXT("/") + X[TEXT("id")].S()), nullptr }); } }
	const FWRJ& F = E[TEXT("fail")];
	for (int32 i = 0; i < F.Keys.Num(); ++i) { if (F.Vals[i].IsObj()) { Ends.Add({ F.Vals[i][TEXT("title")].S(), Go(TEXT("fail:") + F.Keys[i]), nullptr }); } }
	Buttons(Ends);
}

void SWRDebug::PageRun()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	UWRGame* G = Game();
	const FWRData* Data = G->GetData();
	if (Dir->IsMenu()) { Heading(TEXT("This run")); Note(TEXT("No run has been started. Start one, or pick a place under Go to.")); return; }
	const auto Do = [this, Dir](TFunction<void(UWRGame&)> Change) { UWRGame* X = Game(); if (X && Dir.IsValid()) { Change(*X); Dir->DebugChanged(); } };
	const auto Row = [&](const FString& Label, double Min, double Max, TFunction<int32(const UWRGame&)> Get, TFunction<void(UWRGame&, int32)> Set)
	{
		Slider(Label, FString(), Min, Max, 1, [this, Get]() { const UWRGame* X = Game(); return X ? (double)Get(*X) : 0.0; }, [Do, Set](double V) { const int32 N = FMath::RoundToInt32(V); Do([Set, N](UWRGame& X) { Set(X, N); }); });
	};

	Heading(TEXT("Supplies"), TEXT("Counts at once. What a choice on screen costs was worked out before: use the button to play the scene again."));
	for (const FWRJ& R : Data->Config[TEXT("resources")].Arr)
	{
		const FString Id = R[TEXT("id")].S();
		Row(R[TEXT("label")].S(), 0, 40, [Id](const UWRGame& X) { return X.GetRes(Id); }, [Id](UWRGame& X, int32 N) { X.DebugRes(Id, N); });
	}
	Row(TEXT("Morale"), 0, G->GetMoraleMax(), [](const UWRGame& X) { return X.GetMorale(); }, [](UWRGame& X, int32 N) { X.DebugMorale(N); });
	if (G->GetHoursLeft() >= 0) { Row(TEXT("Hours until the harbor freezes"), 0, 160, [](const UWRGame& X) { return X.GetHoursLeft(); }, [](UWRGame& X, int32 N) { X.DebugHours(N); }); }
	Row(TEXT("Awake at night events"), 0, 2, [](const UWRGame& X) { return X.DebugWatchers; }, [](UWRGame& X, int32 N) { X.DebugWatchers = N; });
	Row(TEXT("Pages from 1911 you know"), 0, Data->Names1911[TEXT("pages")].Len(), [](const UWRGame& X) { return X.DebugGetPages(); }, [](UWRGame& X, int32 N) { X.DebugPages(N); });
	if (G->GetDay() > 0 && G->GetSeenEvents().Num())
	{
		const FString Last = G->GetSeenEvents().Last();
		Buttons({ { TEXT("Play again: ") + G->FindEvent(Last)[TEXT("title")].S(), [Dir, Last]() { if (AWRDirector* D = Dir.Get()) { D->DebugEvent(Last); } }, nullptr } }, 1);
	}

	Heading(TEXT("Weather"));
	TArray<FButton> List;
	for (const FWRJ& W : Data->Config[TEXT("weather")].Arr)
	{
		const FString Id = W[TEXT("id")].S();
		List.Add({ W[TEXT("label")].S(), [Do, Id]() { Do([Id](UWRGame& X) { X.DebugWeather(Id); }); }, [this, Id]() { const UWRGame* X = Game(); return X && X->GetWeatherId() == Id; } });
	}
	Buttons(List, 4);

	Heading(TEXT("The car"));
	if (!G->HasCar()) { Note(TEXT("There is none yet. Anything under Go to gives you one.")); }
	else
	{
		Row(TEXT("Condition"), 0, G->GetCarConditionMax(), [](const UWRGame& X) { return X.GetCarCondition(); }, [](UWRGame& X, int32 N) { X.DebugCarCondition(N); });
		List.Reset();
		for (const FWRJ* C : G->DebugCars())
		{
			const FString Id = (*C)[TEXT("id")].S();
			List.Add({ FString::Printf(TEXT("%s (%d seats)"), *(*C)[TEXT("label")].S(), (*C)[TEXT("seats")].I()), [Do, Id]() { Do([Id](UWRGame& X) { X.DebugCar(Id); }); }, [this, Id]() { const UWRGame* X = Game(); return X && X->GetCarId() == Id; } });
		}
		Buttons(List, 2);
		Note(TEXT("If there are fewer seats, the last ones to get in stay behind."));
	}

	Heading(TEXT("Things you have"));
	List.Reset();
	for (const FWRJ& I : Data->Config[TEXT("items")].Arr)
	{
		const FString Id = I[TEXT("id")].S();
		List.Add({ I[TEXT("label")].S(), [Do, Id]() { Do([Id](UWRGame& X) { X.DebugItem(Id, !X.DebugHasItem(Id)); }); }, [this, Id]() { const UWRGame* X = Game(); return X && X->DebugHasItem(Id); } });
	}
	Buttons(List);
}

void SWRDebug::PagePeople()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	UWRGame* G = Game();
	const FWRData* Data = G->GetData();
	if (Dir->IsMenu()) { Heading(TEXT("People")); Note(TEXT("No run has been started. Start one, or pick a place under Go to.")); return; }
	const bool bRiding = G->GetDay() > 0 && G->HasCar();
	const auto Do = [this, Dir](TFunction<void(UWRGame&)> Change) { UWRGame* X = Game(); if (X && Dir.IsValid()) { Change(*X); Dir->DebugChanged(); } };
	const TArray<FString> In = G->GetPartyIds();

	Heading(TEXT("In the car"), bRiding ? FString::Printf(TEXT("%d of %d seats beside yours are taken. Lit names are in: press one to put them out or bring them back, even from the dead."), In.Num(), G->GetCarSeats()) : FString(TEXT("Nobody is on the road yet. This works once a day has begun.")));
	TArray<FButton> List;
	for (const FString& Id : G->GetAllCompanionIds())
	{
		const FWRPerson* P = G->DebugPerson(Id);
		if (!P || !bRiding) { continue; }
		List.Add({ P->Short + (P->bAlive ? TEXT("") : TEXT(" (dead)")), [Do, Id]() { Do([Id](UWRGame& X) { if (X.GetPartyIds().Contains(Id)) { X.DebugLeave(Id); } else { X.DebugJoin(Id); } }); }, [this, Id]() { const UWRGame* X = Game(); return X && X->GetPartyIds().Contains(Id); } });
	}
	Buttons(List);

	if (bRiding)
	{
		Heading(TEXT("Who is not who they were"), TEXT("One Over: the passenger who may not be human. Nothing on screen gives it away."));
		TArray<FButton> Over = { { TEXT("Nobody"), [Do]() { Do([](UWRGame& X) { X.DebugOver(FString()); }); }, [this]() { const UWRGame* X = Game(); return X && X->DebugGetOver().IsEmpty(); } } };
		for (const FString& Id : In) { Over.Add({ G->DebugPerson(Id)->Short, [Do, Id]() { Do([Id](UWRGame& X) { X.DebugOver(Id); }); }, [this, Id]() { const UWRGame* X = Game(); return X && X->DebugGetOver() == Id; } }); }
		Buttons(Over, 4);
	}

	TArray<FString> Everybody = { TEXT("player") };
	Everybody.Append(bRiding ? In : G->GetAllCompanionIds());
	const FWRJ& Bond = Data->Config[TEXT("bond")];
	for (const FString& Id : Everybody)
	{
		const FWRPerson* P = G->DebugPerson(Id);
		if (!P) { continue; }
		const bool bYou = Id == TEXT("player");
		Heading(bYou ? FString(TEXT("You")) : P->Name);
		const auto Row = [&](const FString& Label, const FString& Hint, double Min, double Max, const FString& What, TFunction<int32(const FWRPerson&)> Get)
		{
			Slider(Label, Hint, Min, Max, 1, [this, Id, Get]() { const UWRGame* X = Game(); const FWRPerson* Pn = X ? X->DebugPerson(Id) : nullptr; return Pn ? (double)Get(*Pn) : 0.0; },
				[Do, Id, What](double V) { const int32 N = FMath::RoundToInt32(V); Do([Id, What, N](UWRGame& X) { X.DebugSet(Id, What, N); }); });
		};
		const auto Check = [&](const FString& Label, const FString& What, TFunction<bool(const FWRPerson&)> Get)
		{
			Switch(Label, FString(), [this, Id, Get]() { const UWRGame* X = Game(); const FWRPerson* Pn = X ? X->DebugPerson(Id) : nullptr; return Pn && Get(*Pn); }, [Do, Id, What](bool bOn) { Do([Id, What, bOn](UWRGame& X) { X.DebugSet(Id, What, bOn ? 1 : 0); }); });
		};
		if (!bYou) { Row(TEXT("Trust in you"), TEXT("Low trust means they refuse, steal or leave."), Bond[TEXT("min")].I(), Bond[TEXT("max")].I(), TEXT("trust"), [](const FWRPerson& X) { return X.Bond; }); }
		Row(TEXT("Hunger"), TEXT("At the highest they starve the next morning."), 0, G->DebugMaxHunger(), TEXT("hunger"), [](const FWRPerson& X) { return X.Hunger; });
		Row(TEXT("Hurt or sick"), TEXT("0 is well, 1 hurt, 2 critical. It gets worse every night without medicine."), 0, 2, TEXT("health"), [](const FWRPerson& X) { return X.Health; });
		Check(TEXT("It is a fever, not a wound"), TEXT("sick"), [](const FWRPerson& X) { return X.Kind == TEXT("sick"); });
		Check(TEXT("Worn out"), TEXT("tired"), [](const FWRPerson& X) { return X.bTired; });
		if (!bYou && G->GetCrew().FindId(Id)[TEXT("secret")].Truthy()) { Check(TEXT("Their secret is out"), TEXT("known"), [](const FWRPerson& X) { return X.Flags.FindRef(TEXT("known")) > 0; }); }
	}
}

void SWRDebug::PageEvent()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	UWRGame* G = Game();
	if (Dir->IsMenu() || !G->GetSeenEvents().Num()) { Heading(TEXT("This event")); Note(TEXT("No event has come up in this run yet. Pick one under Go to.")); return; }
	const FString Id = G->GetSeenEvents().Last();
	const FWRJ& E = G->FindEvent(Id);
	Heading(E[TEXT("title")].S(), TEXT("The odds of what follows each choice. Twice the number is twice as likely; 0 is never, as long as another one is left. Kept like every slider. \"Only if\" means it can happen only in some runs."));
	Buttons({ { TEXT("Play it again"), [Dir, Id]() { if (AWRDirector* D = Dir.Get()) { D->DebugEvent(Id); } }, nullptr } }, 1);
	if (G->GetData()->Events.FindId(Id).IsNull()) { Note(TEXT("The game built this event for this run, so it has no numbers of its own. The parts are in parts.json.")); return; }
	const FString Path = TEXT("events/") + Id;
	if (E[TEXT("deck")].S() == TEXT("road") || E[TEXT("deck")].S() == TEXT("night")) { Value(TEXT("How often this event comes up"), Path + TEXT("/weight"), 0, 12, 0.5, 1); }
	for (const FWRJ& C : E[TEXT("choices")].Arr)
	{
		const FWRJ& L = C[TEXT("label")];
		Heading(DbExcerpt(L));
		const TArray<FWRJ>& Out = C[TEXT("outcomes")].Arr;
		if (Out.Num() < 2) { Note(TEXT("Always ends the same way: ") + (Out.Num() ? DbExcerpt(Out[0][TEXT("text")]) : FString())); continue; }
		for (int32 i = 0; i < Out.Num(); ++i)
		{
			Value((Out[i][TEXT("if")].Truthy() ? TEXT("(only if) ") : TEXT("")) + DbExcerpt(Out[i][TEXT("text")]), FString::Printf(TEXT("%s/choices/%s/outcomes/%d/w"), *Path, *C[TEXT("id")].S(), i), 0, 10, 0.5, 1, Out[i][TEXT("see")].S());
		}
	}
}

void SWRDebug::PagePlace()
{
	AWRDirector* D = Director.Get();
	const FString Stage = D->GetPlace();
	Heading(TEXT("This place: ") + Stage.Replace(TEXT("_"), TEXT(" ")), TEXT("Only where you are now, and every time you come back here."));
	if (!D->HasPlaceLight()) { Note(TEXT("This place has no light of its own to set. The sliders below work here too.")); return; }
	const auto Row = [&](const TCHAR* Label, const TCHAR* What, double Min, double Max, double Step, const TCHAR* Hint = TEXT(""))
	{
		Value(Label, TEXT("scenes/") + Stage + TEXT("/") + What, Min, Max, Step, D->PlaceDefault(Stage, What), Hint);
	};
	Row(TEXT("Moonlight"), TEXT("moon"), 0, 1.5, 0.01);
	Row(TEXT("Moon: from which side"), TEXT("moonturn"), -180, 180, 5);
	Row(TEXT("Moon: how high"), TEXT("moonheight"), -90, 0, 1, TEXT("-90 is straight above."));
	Row(TEXT("Brightness"), TEXT("exposure"), -2, 4, 0.05);
	Row(TEXT("Light on faces"), TEXT("fill"), 0, 6, 0.05);
	Row(TEXT("Light on faces: from which side"), TEXT("fillturn"), -180, 360, 5);
	Row(TEXT("Headlights"), TEXT("lamps"), 0, 4, 0.05);
	Row(TEXT("Light inside the car"), TEXT("cabin"), 0, 4, 0.05);
	Row(TEXT("How much wind is heard"), TEXT("wind"), 0, 1, 0.05);
	Row(TEXT("The sound of the place"), TEXT("sound"), 0, 2, 0.05);
}

void SWRDebug::PageShot()
{
	const AWRDirector* D = Director.Get();
	const FString Key = D->GetShotKey();
	Heading(TEXT("The camera you are looking through"), Key.IsEmpty() ? TEXT("This picture belongs to a cinematic or a walk and cannot be moved here. The sliders below work.")
		: TEXT("Moves only this one, and it stays that way."));
	if (Key.IsEmpty()) { return; }
	TWeakObjectPtr<AWRDirector> Dir = Director;
	Page->AddSlot().Padding(0, 0, 8, 5)
	[
		SNew(STextBlock).Font(DbFont(11, TEXT("Bold"))).AutoWrapText(true).ColorAndOpacity(DbAmber)
		.Text(FText::FromString(TEXT("Somebody is in close-up now, so these sliders show nothing yet. Let the line end, then freeze the scene.")))
		.Visibility_Lambda([Dir]() { const AWRDirector* X = Dir.Get(); return X && X->IsCloseUp() ? EVisibility::Visible : EVisibility::Collapsed; })
	];
	Value(TEXT("Nearer (centimeters)"), Key + TEXT("ahead"), -400, 400, 5, 0);
	Value(TEXT("To the right"), Key + TEXT("side"), -400, 400, 5, 0);
	Value(TEXT("Higher"), Key + TEXT("up"), -150, 300, 5, 0);
	Value(TEXT("Turn right (degrees)"), Key + TEXT("turn"), -60, 60, 1, 0);
	Value(TEXT("Look up"), Key + TEXT("tilt"), -40, 40, 1, 0);
	Value(TEXT("Lens"), Key + TEXT("lens"), 0.5, 1.6, 0.02, 1, TEXT("Below 1 is closer, above 1 shows more."));
}

void SWRDebug::PageSound()
{
	TWeakObjectPtr<AWRDirector> Dir = Director;
	UWRGame* G = Game();
	Heading(TEXT("Volumes"), TEXT("The same as in Settings."));
	static const TCHAR* Names[] = { TEXT("Overall"), TEXT("Music"), TEXT("Sound effects"), TEXT("Voices") };
	for (int32 Bus = 0; Bus < 4; ++Bus)
	{
		Slider(Names[Bus], FString(), 0, 1, 0.05, [Dir, Bus]() { const AWRDirector* D = Dir.Get(); return D && D->GetAudio() ? (double)D->GetAudio()->GetBus(Bus) : 0.0; },
			[Dir, Bus](double V) { if (AWRDirector* D = Dir.Get()) { if (D->GetAudio()) { D->GetAudio()->SetBus(Bus, (float)V); } } });
	}
	Heading(TEXT("How loud each voice is"), TEXT("Heard from their next line on. 1 is as it was recorded."));
	Value(TEXT("You"), TEXT("voice/player"), 0, 2.5, 0.05, 1);
	for (const FWRJ& C : G->GetCrew().Arr) { Value(C[TEXT("short")].S(), TEXT("voice/") + C[TEXT("id")].S(), 0, 2.5, 0.05, 1); }
	const FWRJ& Others = G->GetData()->Config[TEXT("speakers")];
	Heading(TEXT("Strangers and the radio"));
	for (int32 i = 0; i < Others.Keys.Num(); ++i)
	{
		// two of them are called the same on screen
		int32 Same = 0;
		for (const FWRJ& Name : Others.Vals) { Same += Name.S() == Others.Vals[i].S() ? 1 : 0; }
		const FString Label = Same > 1 ? FString::Printf(TEXT("%s (%s)"), *Others.Vals[i].S(), *Others.Keys[i].Replace(TEXT("_"), TEXT(" "))) : Others.Vals[i].S();
		Value(Label, TEXT("voice/") + Others.Keys[i], 0, 2.5, 0.05, 1);
	}
}
