#include "SWRHud.h"
#include "WRDirector.h"
#include "WRGame.h"
#include "Brushes/SlateColorBrush.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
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
	const FSlateFontInfo Small = Font(10);
	for (const FWRMapNode& N : Nodes)
	{
		const FVector2D P = ToLocal(N.X, N.Y);
		const float S = N.bCurrent ? 16.f : (N.bReachable ? 12.f : 9.f);
		const FLinearColor C = N.bCurrent ? ColAmber : (N.bReachable ? FLinearColor::White : (N.bVisited ? FLinearColor(0.55f, 0.7f, 1.f) : FLinearColor(0.42f, 0.46f, 0.52f)));
		FSlateDrawElement::MakeBox(Out, LayerId + 1, Geo.ToPaintGeometry(FVector2D(S, S), FSlateLayoutTransform(P - FVector2D(S * 0.5f, S * 0.5f))), White(), ESlateDrawEffect::None, C);
		const float LabelW = N.Name.Len() * 5.9f;
		FSlateDrawElement::MakeText(Out, LayerId + 2, Geo.ToPaintGeometry(FVector2D(LabelW + 10, 16), FSlateLayoutTransform(FVector2D(FMath::Clamp(P.X - LabelW * 0.5f, 2.f, Size.X - LabelW - 4.f), P.Y + S * 0.5f + 2))),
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

void SWRHud::Construct(const FArguments& InArgs)
{
	Director = InArgs._Director;
	SetVisibility(EVisibility::SelfHitTestInvisible);
	Rebuild();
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
	EndScroll.Reset();
	if (UWRGame* G = Game())
	{
		const FWRScreen& S = G->GetScreen();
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
	// The list is rebuilt for each new name; nudge it to the bottom once it has been laid out.
	if (ScrollFrames > 0)
	{
		--ScrollFrames;
		if (EndScroll.IsValid()) { EndScroll->ScrollToEnd(); }
	}
	if (G && G->GetScreen().Type == EWRScreenType::Ending && Revealed < RevealTotal)
	{
		RevealClock += InDeltaTime;
		const float Wait = Revealed == 0 ? 3.0f : 1.15f;
		if (RevealClock >= Wait)
		{
			RevealClock = 0.f;
			++Revealed;
			Rebuild();
			ScrollFrames = 4;
		}
	}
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
	const bool bBars = S.Cine == TEXT("scene");
	TWeakObjectPtr<AWRDirector> Dir = Director;

	TSharedRef<SOverlay> Root = SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible);

	// letterbox bars for the scenes that are staged as cinematics
	if (bBars)
	{
		Root->AddSlot().VAlign(VAlign_Top)[SNew(SBox).HeightOverride(96).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(White()).ColorAndOpacity(FLinearColor::Black)]];
		Root->AddSlot().VAlign(VAlign_Bottom)[SNew(SBox).HeightOverride(96).Visibility(EVisibility::HitTestInvisible)[SNew(SImage).Image(White()).ColorAndOpacity(FLinearColor::Black)]];
	}
	// fade used for cuts between stages and for deaths
	Root->AddSlot()
	[
		SNew(SImage).Image(White()).Visibility(EVisibility::HitTestInvisible)
		.ColorAndOpacity_Lambda([Dir]() { const AWRDirector* D = Dir.Get(); return FSlateColor(FLinearColor(0, 0, 0, D ? D->GetFadeAlpha() : 0.f)); })
	];

	Root->AddSlot().VAlign(VAlign_Top).HAlign(HAlign_Fill)[BuildStatus()];
	if (Dir.IsValid() && Dir->IsWalking())
	{
		// on foot: nothing to click, everything is drawn by the walk overlay
		Root->AddSlot()[SNew(SWRWalk).Director(Director)];
	}
	else if (!bEnding)
	{
		if (G->GetDay() > 0) { Root->AddSlot().VAlign(VAlign_Top).HAlign(HAlign_Right).Padding(0, 86, 24, 0)[BuildMap()]; }
		Root->AddSlot().VAlign(VAlign_Bottom).HAlign(HAlign_Center).Padding(0, 0, 0, 30)[BuildPanel()];
	}
	else
	{
		Root->AddSlot().VAlign(VAlign_Fill).HAlign(HAlign_Right).Padding(0, 86, 28, 28)[BuildEnding()];
	}
	ChildSlot[Root];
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
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 6, 0)[Text(Label.ToUpper(), 10, ColDim, TEXT("Bold"), false)]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Text(Value, 15, Color, TEXT("Bold"), false)]
		];
	};
	auto Low = [](int32 V, int32 Warn) { return V <= 0 ? ColRed : (V <= Warn ? ColAmber : ColText); };

	Stat(TEXT("Day"), G->GetDay() > 0 ? FString::FromInt(G->GetDay()) : FString(TEXT("0")));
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
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Text(P.Name, 14, FLinearColor::White, TEXT("Bold"), false)];
		if (!P.Skill.IsEmpty())
		{
			Chip->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7, 0, 0, 0)[Text(P.Skill + TEXT(" / ") + P.Flaw, 12, ColDim, TEXT("Regular"), false)];
			Chip->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7, 0, 0, 0)
				[Text(FString::Printf(TEXT("bond %s%d"), P.Bond > 0 ? TEXT("+") : TEXT(""), P.Bond), 12, P.Bond > 0 ? ColGood : (P.Bond < 0 ? ColRed : ColDim), TEXT("Bold"), false)];
		}
		Chip->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(7, 0, 0, 0)[Text(P.Condition, 12, bFine ? ColGood : (bBad ? ColRed : ColAmber), TEXT("Regular"), false)];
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
			+ SVerticalBox::Slot().AutoHeight()[Text(TEXT("THE ROAD TO PORT ANSEL"), 10, ColDim, TEXT("Bold"))]
			+ SVerticalBox::Slot().FillHeight(1.f)[SNew(SWRMap).Director(Director)],
			FMargin(10, 8), FLinearColor(0.f, 0.004f, 0.01f, 0.72f))
	];
}

// ------------------------------------------------------------------ lower third

TSharedRef<SWidget> SWRHud::BuildPanel()
{
	UWRGame* G = Game();
	const FWRScreen& S = G->GetScreen();

	TSharedRef<SScrollBox> Paras = SNew(SScrollBox);
	for (const FString& P : S.Paras)
	{
		Paras->AddSlot().Padding(0, 0, 14, 9)[Text(P, 17)];
	}
	if (S.Notes.Num())
	{
		Paras->AddSlot().Padding(0, 2, 14, 6)[Text(FString::Join(S.Notes, TEXT("   \u00B7   ")), 15, ColAmber, TEXT("Bold"))];
	}

	TSharedRef<SWidget> Body = S.Type == EWRScreenType::Pick ? BuildPickBody() : (S.Type == EWRScreenType::Ration ? BuildRationBody() : (S.Type == EWRScreenType::Scavenge ? BuildScavengeBody() : BuildSceneBody()));

	return SNew(SBox).WidthOverride(1360)
	[
		Panel(
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 10)[Text(S.Title, 30, FLinearColor::White, TEXT("Bold"))]
			+ SVerticalBox::Slot().AutoHeight().MaxHeight(300)[Paras]
			+ SVerticalBox::Slot().AutoHeight().MaxHeight(330).Padding(0, 10, 0, 0)[Body])
	];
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
			SNew(SButton).ButtonStyle(&GoStyle())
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
			SNew(SButton).ButtonStyle(bSingle ? &GoStyle() : &ChoiceStyle()).IsEnabled(!C.bLocked)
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
			SNew(SButton).ButtonStyle(bOn ? &OnStyle() : &ChoiceStyle()).IsEnabled(!bFull)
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
		SNew(SButton).ButtonStyle(&GoStyle()).IsEnabled(bEnough)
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
					SNew(SButton).ButtonStyle(bOn ? &OnStyle() : &ChoiceStyle()).HAlign(HAlign_Center)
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
			SNew(SButton).ButtonStyle(&GoStyle()).IsEnabled(bCan)
			.OnClicked_Lambda([Dir, Levels]() { if (AWRDirector* D = Dir.Get()) { D->GiveRations(Levels); } return FReply::Handled(); })
			[Text(TEXT("Hand them out"), 17, FLinearColor::White, TEXT("Bold"))]
		]
	];
	return List;
}

// ------------------------------------------------------------------ ending

TSharedRef<SWidget> SWRHud::BuildEnding()
{
	UWRGame* G = Game();
	const FWRScreen& S = G->GetScreen();
	TWeakObjectPtr<AWRDirector> Dir = Director;
	const bool bArrived = S.Result == TEXT("arrived");

	TSharedRef<SScrollBox> Box = SNew(SScrollBox);
	Box->AddSlot().Padding(0, 0, 16, 12)[Text(S.Title, 36, FLinearColor::White, TEXT("Bold"))];
	for (const FString& P : S.Paras) { Box->AddSlot().Padding(0, 0, 16, 10)[Text(P, 17)]; }
	for (const FString& P : S.BadParas) { Box->AddSlot().Padding(0, 0, 16, 10)[Text(P, 17, FLinearColor(0.9f, 0.78f, 0.74f))]; }

	// Everything below arrives one piece at a time.
	TArray<TSharedRef<SWidget>> Timed;
	Timed.Add(SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 2)[Text(S.LedgerTitle.ToUpper(), 22, ColAmber, TEXT("Bold"))]
		+ SVerticalBox::Slot().AutoHeight()[Text(S.LedgerIntro, 15, ColDim, TEXT("Italic"))]);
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
				+ SVerticalBox::Slot().AutoHeight()[Text(E.Text, 15, ColText)]);
		}
	}
	if (!S.PlayerText.IsEmpty())
	{
		Timed.Add(SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)[Text(S.PlayerText, 17, FLinearColor::White)]);
	}
	Timed.Add(SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 18, 0, 0)
		[
			Text(FString::Printf(TEXT("%s   \u00B7   Seed %lld"), bArrived ? TEXT("You reached the coast.") : (S.Result == TEXT("what_you_ate") ? TEXT("You reached the coast.") : TEXT("The road ends here.")), S.Seed), 13, ColDim)
		]);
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
					SNew(SButton).ButtonStyle(&ChoiceStyle()).Visibility(bAll ? EVisibility::Collapsed : EVisibility::Visible)
					.OnClicked_Lambda([this]() { Revealed = RevealTotal; Rebuild(); return FReply::Handled(); })
					[Text(TEXT("Show all"), 15, ColText, TEXT("Bold"))]
				]
				+ SHorizontalBox::Slot().AutoWidth()
				[
					SNew(SButton).ButtonStyle(&GoStyle())
					.OnClicked_Lambda([Dir]() { if (AWRDirector* D = Dir.Get()) { D->NewRun(); } return FReply::Handled(); })
					[Text(TEXT("New run"), 17, FLinearColor::White, TEXT("Bold"))]
				]
			],
			FMargin(30, 24), FLinearColor(0.f, 0.004f, 0.01f, 0.86f))
	];
}
